/*
 * Copyright 2002-2011 the original author or authors.
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package org.springframework.scheduling.support;

import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;

import org.junit.Test;

import static org.junit.Assert.*;

public class CronSequenceGeneratorTests {

	@Test  // CVE-2024-38820
	public void testWeekdayNamesAreNotSensitiveToDefaultLocale() {
		Locale original = Locale.getDefault();
		try {
			Locale.setDefault(new Locale("tr", "TR"));
			TimeZone timeZone = TimeZone.getDefault();
			Date start = new Date(2012, 6, 1, 9, 0);
			Date expected = new CronSequenceGenerator("0 0 0 * * 5", timeZone).next(start);
			assertEquals(expected, new CronSequenceGenerator("0 0 0 * * FRI", timeZone).next(start));
			assertEquals(expected, new CronSequenceGenerator("0 0 0 * * fri", timeZone).next(start));
			assertEquals(expected, new CronSequenceGenerator("0 0 0 * * Fri", timeZone).next(start));
		}
		finally {
			Locale.setDefault(original);
		}
	}

}
